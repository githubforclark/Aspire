import React, { useState } from 'react';

const Login = ({ onLoginSuccess }) => {
    const [isRegistering, setIsRegistering] = useState(false);
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async (event) => {
        event.preventDefault();
        setError('');
        setIsLoading(true);

        // ✨ 核心修正：使用我们与 Vite 代理约定的 /api 前缀 ✨
        // 这样，Vite 就会拦截这个请求，并将其转发给 Django 服务器。
        const url = isRegistering ? '/api/Users/register/' : '/api/Users/login/';
        
        try {
            // Vite 的代理会将这个请求转发到 http://127.0.0.1:8111/Users/api/register/
            const response = await fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });

            const data = await response.json();

            if (response.ok) {
                if (isRegistering) {
                    alert('注册成功！现在请使用新账户登录。');
                    setIsRegistering(false); // 切换回登录表单
                } else {
                    onLoginSuccess(); // 在父组件中触发登录
                }
            } else {
                setError(data.message || '操作失败，请重试');
            }
        } catch (err) {
            setError('网络错误，请检查您的后端服务器是否正在运行');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="login-container">
            <div className="login-box">
                <h1 className="login-title">Aspire V2</h1>
                <p className="login-subtitle">Cosmic Roulette</p>

                {error && <p className="error-message">{error}</p>}

                <form className="login-form" onSubmit={handleSubmit}>
                    <div className="input-group">
                        <label htmlFor="username">Username</label>
                        <input 
                            type="text" 
                            id="username" 
                            name="username" 
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            required 
                        />
                    </div>
                    <div className="input-group">
                        <label htmlFor="password">Password</label>
                        <input 
                            type="password" 
                            id="password" 
                            name="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>
                    <button type="submit" className="login-button" disabled={isLoading}>
                        {isLoading ? 'Processing...' : (isRegistering ? 'Register' : 'Enter the Chamber')}
                    </button>
                </form>

                <div className="toggle-form">
                    {isRegistering ? (
                        <p>Already have an account? <button onClick={() => setIsRegistering(false)}>Login</button></p>
                    ) : (
                        <p>No account? <button onClick={() => setIsRegistering(true)}>Create one</button></p>
                    )}
                </div>
            </div>
        </div>
    );
};

export default Login;